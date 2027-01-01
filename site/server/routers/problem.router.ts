import { router, publicProcedure, adminProcedure } from "../trpc";
import { z } from "zod";
import * as problemService from "../../lib/services/problem.service";
import { transformProblemWithRelations } from "../../lib/transforms";
import { tag_role, programming_language, drill_type } from "../../src/generated/prisma/enums";

export const problemRouter = router({
  list: publicProcedure.query(async () => {
    const problems = await problemService.unsafe_listProblems();
    return problems.map(transformProblemWithRelations);
  }),

  listPaged: publicProcedure
    .input(
      z.object({
        page: z.number().int().min(1).optional(),
        pageSize: z.number().int().min(1).max(200).optional(),
        fullView: z.boolean().optional(),
        greatOnly: z.boolean().optional(),
        leetgoat222Only: z.boolean().optional(),
        leetgoatAdvancedOnly: z.boolean().optional(),
        platformId: z.string().optional(),
        platformDifficulty: z.string().optional(),
        // 1-10, or 0 for problems with no normalized difficulty yet
        normalizedDifficulty: z.number().int().min(0).max(10).optional(),
        tagId: z.string().optional(),
        tagRoles: z
          .object({
            core: z.boolean().optional(),
            secondary: z.boolean().optional(),
            mention: z.boolean().optional(),
          })
          .optional(),
        sortBy: z.enum(["createdAt", "problemId"]).optional(),
        sortDir: z.enum(["asc", "desc"]).optional(),
        search: z.string().max(200).optional(),
      })
    )
    .query(async ({ input }) => {
      const { items, total } = await problemService.unsafe_listProblemsPaged(input);
      return {
        items: items.map(transformProblemWithRelations),
        total,
      };
    }),

  getById: publicProcedure.input(z.object({ id: z.string() })).query(async ({ input }) => {
    const problem = await problemService.unsafe_getProblemById(input.id);
    if (!problem) return null;
    return transformProblemWithRelations(problem);
  }),

  create: adminProcedure
    .input(
      z.object({
        platformId: z.string(),
        title: z.string().min(1),
        url: z.string().url(),
        isGreatProblem: z.boolean(),
        isLeetgoat222: z.boolean(),
        isLeetgoatAdvanced: z.boolean(),
        platformProblemId: z.string().optional(),
        platformDifficulty: z.string().optional(),
        normalizedDifficulty: z.number().int().min(1).max(10).optional(),
        simplifiedStatement: z.string().optional(),
        notes: z.string().optional(),
        drillType: z.nativeEnum(drill_type).nullable().optional(),
        drillNotes: z.string().optional(),
        implementGroupId: z.string().nullable().optional(),
        mindsolveGroupId: z.string().nullable().optional(),
        tags: z
          .array(
            z.object({
              tagId: z.string(),
              role: z.enum(["core", "secondary", "mention"]).optional(),
              tagDifficulty: z.number().int().min(1).max(10).optional(),
              isInstructive: z.boolean().optional(),
            })
          )
          .optional(),
        solutions: z
          .array(
            z.object({
              submissionUrl: z.string().url().optional().or(z.literal("")),
              language: z.nativeEnum(programming_language),
              githubUrl: z.string().url().optional().or(z.literal("")),
            })
          )
          .optional(),
      })
    )
    .mutation(async ({ input }) => {
      const problem = await problemService.unsafe_createProblem(input);
      return transformProblemWithRelations(problem);
    }),

  update: adminProcedure
    .input(
      z.object({
        id: z.string(),
        platformId: z.string().optional(),
        title: z.string().min(1).optional(),
        url: z.string().url().optional(),
        isGreatProblem: z.boolean().optional(),
        isLeetgoat222: z.boolean().optional(),
        isLeetgoatAdvanced: z.boolean().optional(),
        platformProblemId: z.string().optional(),
        platformDifficulty: z.string().optional(),
        normalizedDifficulty: z.number().int().min(1).max(10).optional(),
        simplifiedStatement: z.string().optional(),
        notes: z.string().optional(),
        drillType: z.nativeEnum(drill_type).nullable().optional(),
        drillNotes: z.string().optional(),
        implementGroupId: z.string().nullable().optional(),
        mindsolveGroupId: z.string().nullable().optional(),
        tags: z
          .array(
            z.object({
              tagId: z.string(),
              role: z.nativeEnum(tag_role).optional(),
              tagDifficulty: z.number().int().min(1).max(10).optional(),
              isInstructive: z.boolean().optional(),
            })
          )
          .optional(),
        solutions: z
          .array(
            z.object({
              submissionUrl: z.string().url().optional().or(z.literal("")),
              language: z.nativeEnum(programming_language),
              githubUrl: z.string().url().optional().or(z.literal("")),
            })
          )
          .optional(),
      })
    )
    .mutation(async ({ input }) => {
      const problem = await problemService.unsafe_updateProblem(input);
      return transformProblemWithRelations(problem);
    }),

  delete: adminProcedure.input(z.object({ id: z.string() })).mutation(async ({ input }) => {
    await problemService.unsafe_deleteProblem(input.id);
    return { success: true };
  }),

  markDrilled: adminProcedure
    .input(z.object({ id: z.string() }))
    .mutation(async ({ input }) => {
      const problem = await problemService.unsafe_markDrilled(input.id);
      return transformProblemWithRelations(problem);
    }),

  undoDrilled: adminProcedure
    .input(z.object({ id: z.string() }))
    .mutation(async ({ input }) => {
      const problem = await problemService.unsafe_undoDrilled(input.id);
      return transformProblemWithRelations(problem);
    }),

  /**
   * Categorization view: every Leetcode number from 1 up to the highest number in the DB
   * that has no Leetcode problem row, sorted ascending.
   */
  missingLeetcodeNumbers: adminProcedure.query(async () => {
    const dbProblems = await problemService.unsafe_listLeetcodeProblemNumbers();
    const added = new Set(dbProblems.map((p) => p.number).filter((n): n is number => n !== null));
    const maxNumber = added.size === 0 ? 0 : Math.max(...added);
    const missing: number[] = [];
    for (let number = 1; number <= maxNumber; number++) {
      if (!added.has(number)) missing.push(number);
    }
    return { maxNumber, addedCount: added.size, missing };
  }),

  listByTags: publicProcedure
    .input(
      z.object({
        platformSlug: z.string(),
        tagSlugs: z.array(z.string()),
      })
    )
    .query(async ({ input }) => {
      const problems = await problemService.unsafe_listProblemsByPlatformAndTags(
        input.platformSlug,
        input.tagSlugs
      );
      return problems.map(transformProblemWithRelations);
    }),
});

